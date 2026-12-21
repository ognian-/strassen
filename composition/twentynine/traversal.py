"""Hit-conditioned changes guarded by a same-start stay policy."""

from itertools import product

from ..twentyeight import primes as p
from .common import old


def fit(table):
    best = []
    for i in range(15):
        fixed = [v[(i * 15 + i) * 513][1:] for v in table]
        first = (
            max(x for x, y in fixed),
            sum(y for x, y in fixed),
            (i, i, 512, 512, 1),
        )
        z = first
        count = 0
        for j, k in product(range(15), range(1, 512)):
            if i == j:
                continue
            t = [a[(i * 15 + j) * 513 + k] for a in table]
            for h in sorted({r[0] for r in t})[:-1]:
                for low in (0, 1):
                    change = [(r[0] <= h) == bool(low) for r in t]
                    if any(c and r[1:] >= q for c, r, q in zip(change, t, fixed)):
                        continue
                    s = [r[1:] if c else q for c, r, q in zip(change, t, fixed)]
                    candidate = (
                        max(x for x, y in s),
                        sum(y for x, y in s),
                        (i, j, k, h, low),
                    )
                    count += 1
                    if candidate[:2] < z[:2]:
                        z = candidate
        best.append([z, first, count])
    return best


def run(times, inputs):
    prior = (
        p.get("primes", p.XXV)["windows"]
        + p.get("primes", p.XXVI)["fresh"]
        + p.get("windows")
    )
    out = {}
    with p.TemporaryDirectory() as d:
        exe = p.build(d, "primes", p.HERE)
        for deg in (4, 5):
            train = [a for a in prior if a["degree"] == deg]
            fresh = [a for a in old("windows") if a["degree"] == deg]
            table = p.train(train, exe, 1)
            rows = []
            for omit in [[], [0, 1], [2, 3], [4, 5]]:
                candidates = fit([t for i, t in enumerate(table) if i not in omit])
                peak, area, q = min(c[0] for c in candidates)
                sample = [p.replay(r, q) for i, r in enumerate(train) if i not in omit]
                assert peak == max(x["worst"] for x in sample) and area == sum(
                    x["area"] for x in sample
                )
                test = [train[i] for i in omit] or fresh
                results = [
                    [p.replay(r, q), p.replay(r, (q[0], q[0], q[2]))] for r in test
                ]
                rows.append(
                    dict(
                        omit=omit,
                        candidates=candidates,
                        choice=q,
                        results=results,
                        training=[[x["window"], x["change"]] for x in sample],
                    )
                )
            out[deg] = rows
    return out
