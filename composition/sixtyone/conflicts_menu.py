"""LXI. Common-state deletion with clean messages and one announced retirement."""

from itertools import combinations as choose
from itertools import product
from math import comb

from ..sixty.lagsections import states, union
from .observations import emit


def run():
    roles = [
        f"{a}{b}{c}{d}"
        for a in range(8)
        for b in range(8)
        if b != a
        for c, d in choose([i for i in range(8) if i not in (a, b)], 2)
    ]
    base = (1 << len(roles)) - 1
    refuse = {
        s: sum(1 << j for j, t in enumerate(roles) if not union(s, t))
        for s in states(4)
    }

    def inspect(P):
        products = [base]
        for s in P:
            products.append(products[-1] & refuse[s])
        end = base
        after = []
        for i in reversed(range(len(P))):
            after.append((end & products[i]).bit_count())
            end &= refuse[P[i]]
        return [end.bit_count(), list(reversed(after))]

    patterns = [
        "1 1 1 1 x x x x",
        "1 1 1 1 2 2 2 2",
        "12 12 13 23 1 2 3 3",
        "12 12 34 34 13 14 23 24",
        "12 34 13 24 145 145 235 235",
        "135 135 146 146 236 236 245 245",
        "135 246 124 235 346 451 562 613",
    ]
    plans = []
    for n, letters in enumerate(patterns, 1):
        n = min(n, 6)
        p = [
            sum(1 << j for j, v in enumerate(letters.split()) if str(i) in v)
            for i in range(1, n + 1)
        ]
        plans.append([p, *inspect(p)])
    n_max = 5
    totals = [0] * n_max
    fresh = [[1000] for _ in totals]
    loss = [[1000] for _ in totals]

    def visit(P, groups):
        n = len(P)
        for ns in product(*(range(1 + m) for i, m in groups)):
            if sum(ns) != 4:
                continue
            q = sum(((1 << r) - 1) << i for r, (i, m) in zip(ns, groups, strict=True))
            Q = [*P, q]
            v, w = inspect(Q)
            totals[n] += 1
            if v < fresh[n][0]:
                fresh[n] = [v, Q]
            if max(w) < loss[n][0]:
                loss[n] = [max(w), Q, w]
            if n + 1 < n_max:
                available = []
                for r, (i, m) in zip(ns, groups, strict=True):
                    if r:
                        available.append((i, r))
                    if r < m:
                        available.append((i + r, m - r))
                visit(Q, available)

    visit([], [(0, 8)])
    overlaps = {}
    for a, b in choose(states(4), 2):
        t = (a & b).bit_count()
        r = ((base ^ refuse[a]) & (base ^ refuse[b])).bit_count()
        assert r == t * (15 * (t - 1) + 6 * (4 - t) + t * comb(max(0, t - 1), 2))
        overlaps[str(t)] = r
    return {
        "plans": plans,
        "counts": totals,
        "fresh": fresh,
        "loss": loss,
        "overlap": overlaps,
    }


if __name__ == "__main__":
    emit(run)
