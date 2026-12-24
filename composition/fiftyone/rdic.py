"""Freeze a no-pilot boundary score on the two most frequent sources."""

from itertools import combinations
from time import perf_counter

from ..fortyfive.rdic import run as recolour


def run(times, inputs):
    def compare(evaluate, snapshot, trials, base, caches):
        bill = sum(t[0] for t in base.values())

        def feature(t):
            addr, patch, dest, *_ = t
            g, _adj, c = snapshot[addr]

            def score(C):
                groups = [[0] * 4 for _ in range(max(c.values()) + 1)]
                for i, j in C.items():
                    for k, v in enumerate(g[i]):
                        groups[j][k] |= v
                return [
                    sum((x[k] & y[k]).bit_count() for x, y in combinations(groups, 2))
                    for k in range(4)
                ]

            return [
                *(a - b for a, b in zip(score(c | dict(patch)), score(c))),
                len(dest),
                len(patch),
            ]

        s = perf_counter()
        X = list(map(feature, trials))
        choice = min(
            range(len(X)),
            key=lambda i: (sum(X[i][:4]), max(X[i][:4]), -X[i][4], X[i][5]),
        )
        elapsed = perf_counter() - s
        costs = []
        for i in [choice]:
            for d in caches:
                d.clear()
            s = perf_counter()
            a, p, _, w, b, _ = trials[i]
            assert evaluate({a: p})[:2] == (w, b)
            costs.append(perf_counter() - s)
        return {
            "base": bill,
            "pick": choice,
            "features": elapsed,
            "cold": costs,
            "rows": [[u, v, x, w, b] for x, (u, v, _, w, b, _) in zip(X, trials)],
        }

    from ..fortyfour.rdic import split

    return [
        [
            s,
            recolour(
                times,
                inputs,
                s,
                True,
                trial_limit=64,
                audit_singles=compare,
                reference=split(s)[1][-1],
            ),
        ]
        for s in (7289, 7480)
    ]
