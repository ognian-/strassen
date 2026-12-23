from functools import cache

from ..fortyeight.jets import run as replay


@cache
def union(a, b):
    if not a or not b:
        return a + b
    if a[0] == b[0]:
        return a[:1] + union(a[1:], b[1:])
    return min((a[:1] + union(a[1:], b), b[:1] + union(a, b[1:])), key=len)


def run(times, inputs):
    def inspect(tie, tags, paths):
        a, b = [next(iter(tags([i]))) for i in tie]
        common = [union(x, y) for x, y in zip(a, b)]
        costs = []
        for path in paths:
            bank = {x: {x: 0} for x in (a, b)}
            for layer in [tags(ids) for x, y, ids, j in path[1:-1]]:
                for key, dp in bank.items():
                    bank[key] = {
                        q: min(
                            c + sum(u != v for u, v in zip(q, t)) for t, c in dp.items()
                        )
                        for q in layer
                    }
            costs.append(
                [
                    min(c + sum(u != v for u, v in zip(q, key)) for q, c in dp.items())
                    for key, dp in bank.items()
                ]
            )
        return [
            a,
            b,
            common,
            [[len(x) - len(y) for x, y in zip(common, t)] for t in (a, b)],
            costs,
        ]

    return replay(times, inputs, inspect)
