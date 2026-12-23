"""Pay for one pilot child per split. Predict the rest from the local overlaps."""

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
        pilot = trials[0]
        signal = sum(v - u for a, u, v, _ in pilot[-1] if a[0] in pilot[2])

        def score(i):
            distance = sum(abs(a - b) for a, b in zip(X[i], X[0]))
            return sum(X[i][:4]) + signal / (1 + distance)

        choice = min(range(1, len(X)), key=score)
        elapsed = perf_counter() - s
        costs = []
        for i in [0, choice]:
            for d in caches:
                d.clear()
            s = perf_counter()
            a, p, _, w, b, _ = trials[i]
            assert evaluate({a: p})[:2] == (w, b)
            costs.append(perf_counter() - s)
        return {
            "base": bill,
            "signal": signal,
            "pick": choice,
            "features": elapsed,
            "cold": costs,
            "rows": [[u, v, x, w, b] for x, (u, v, _, w, b, _) in zip(X, trials)],
        }

    return [
        [s, recolour(times, inputs, s, True, trial_limit=64, audit_singles=compare)]
        for s in [11372, 11807]
    ]
