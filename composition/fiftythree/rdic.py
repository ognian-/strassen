"""Commit to a recolouring before evaluating any of the edits."""

from itertools import combinations
from multiprocessing import Pool
from time import perf_counter

from ..fortyfive.rdic import run as recolour
from ..fortyfour.rdic import split

# Next twelve in decreasing multiplicity after the LII training and holdout.
SOURCES = (7377, 5933, 12159, 2569, 4333, 7430, 2622, 5986, 12212, 686, 12639, 7258)


def pick(src):
    ref = split(src)[1][-1]

    def plan(evaluate, snapshot, trials, base, caches):
        if not trials:
            return {"source": src, "baseline": ref[2], "rows": []}

        def primary(t):
            address, patch, dest = t
            g, _, c = snapshot[address]

            def score(C):
                groups = [[0] * 4 for _ in range(1 + max(c.values()))]
                for i, j in C.items():
                    for k, v in enumerate(g[i]):
                        groups[j][k] |= v
                return [
                    sum((x[k] & y[k]).bit_count() for x, y in combinations(groups, 2))
                    for k in range(4)
                ]

            diff = [
                x - y for x, y in zip(score(c | dict(patch)), score(c), strict=True)
            ]
            return [sum(diff), max(diff), -len(dest), len(patch)]

        s = perf_counter()
        values = list(map(primary, trials))
        best = min(values)
        tied = [i for i, v in enumerate(values) if v == best]
        t = perf_counter()
        # Shared aggregate. Read each downstream address once and stop at five.
        bills = {}
        reads = 0

        def feature(i):
            nonlocal reads
            dest = tuple(trials[i][2])
            if dest not in bills:
                bill = 0
                for (k, _), (v, _) in base.items():
                    reads += 1
                    if k in dest:
                        bill += v
                        if bill >= 5:
                            break
                bills[dest] = bill
            return bills[dest]

        chosen = (
            next((i for i in tied if feature(i) >= 5), tied[0])
            if len(tied) > 1
            else tied[0]
        )
        u = perf_counter()
        rows = []
        for i in tied:
            dest = trials[i][2]
            bill = sum(v for (k, _), (v, _) in base.items() if k in dest)
            rows.append([i, bill])
        assert chosen == min(rows, key=lambda a: a[1] < 5)[0]
        # Verify the committed choice cold and only then audit every alternative.
        for cache in caches:
            cache.clear()
        a, p, _ = trials[chosen]
        cold = perf_counter()
        width, paid, _ = evaluate({a: p})
        stop = perf_counter()
        outcomes = [evaluate({a: p})[:2] for a, p, _ in trials]
        assert outcomes[chosen] == (width, paid) and all(
            t[0] == width for t in outcomes
        )
        return {
            "source": src,
            "baseline": ref[2],
            "rows": rows,
            "feature": best,
            "rule": chosen,
            "reads": reads,
            "addresses": len(bills),
            "width": width,
            "times": [t - s, u - t, stop - cold],
            "charges": [v for _, v in outcomes],
        }

    return recolour(
        {}, None, src, True, reference=ref, trial_limit=64, plan_singles=plan
    )


def run(times, inputs):
    with Pool(4) as pool:
        return pool.map(pick, SOURCES)
