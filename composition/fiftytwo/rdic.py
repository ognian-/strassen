"""Freeze a no-pilot boundary score on the two most frequent sources."""

from itertools import combinations
from time import perf_counter

from ..fortyfive.rdic import run as recolour


def collect(job):
    src, model = job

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
                sum(v for (k, _), (v, G) in base.items() if k in dest),
                sum(bool(v) for (k, _), (v, G) in base.items() if k in dest),
                sum(len(G) for (k, _), (v, G) in base.items() if k in dest),
                sum(
                    any((x & y) for x, y in zip(u, w))
                    for (k, _), (v, G) in base.items()
                    if k in dest
                    for u, w in combinations(G, 2)
                ),
                sum(
                    sum((x & y).bit_count() for x, y in zip(u, w))
                    for (k, _), (v, G) in base.items()
                    if k in dest
                    for u, w in combinations(G, 2)
                ),
                sum(
                    sum(sum(z.bit_count() for z in u) for u in G)
                    for (k, _), (v, G) in base.items()
                    if k in dest
                ),
            ]

        s = perf_counter()
        X = list(map(feature, trials))
        choice = min(
            range(len(X)),
            key=lambda i: (sum(X[i][:4]), max(X[i][:4]), -X[i][4], X[i][5]),
        )
        actual = select(X, model) if model else choice
        elapsed = perf_counter() - s
        costs = []
        for i in [actual] if model else []:
            for d in caches:
                d.clear()
            s = perf_counter()
            a, p, _, w, b, _ = trials[i]
            assert evaluate({a: p})[:2] == (w, b)
            costs.append(perf_counter() - s)
        return {
            "base": bill,
            "pick": choice,
            "new": actual,
            "features": elapsed,
            "cold": costs,
            "rows": [[u, v, x, w, b] for x, (u, v, _, w, b, _) in zip(X, trials)],
        }

    from ..fortyfour.rdic import split

    ref = split(src)[1][-1]
    return recolour(
        {}, None, src, True, trial_limit=64, audit_singles=compare, reference=ref
    )


def select(X, model):
    j, r, d = model
    return min(
        range(len(X)),
        key=lambda i: (
            sum(X[i][:4]),
            max(X[i][:4]),
            -X[i][4],
            X[i][5],
            int(d * (X[i][j] - r) < 0),
        ),
    )


def run(times, inputs):
    from multiprocessing import Pool

    from .common import old

    train = [7289, 7480]
    held = [4387, 4243, 541, 634]
    with Pool(4) as pool:
        learn = pool.map(collect, [(s, None) for s in train])
        for z, (_, prior) in zip(learn, old("rdic")):
            assert z["pick"] == prior["pick"] and [r[-1] for r in z["rows"]] == [
                r[-1] for r in prior["rows"]
            ]

        def fit():
            for j in range(6, 12):
                for v in sorted({r[2][j] for z in learn for r in z["rows"]}):
                    for d in (1, -1):
                        model = (j, v, d)
                        if all(
                            z["rows"][select([r[2] for r in z["rows"]], model)][-1]
                            == min(r[-1] for r in z["rows"])
                            for z in learn
                        ):
                            return model

        model = fit()
        frozen = model or (6, 1, 1)
        test = pool.map(collect, [(s, frozen) for s in held])
    return {
        "fitted": model,
        "rule": frozen,
        "training": [
            [s, select([r[2] for r in z["rows"]], frozen), z]
            for s, z in zip(train, learn)
        ],
        "held": list(zip(held, test)),
    }
