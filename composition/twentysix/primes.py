"""Piecewise constant hit curves on all stopping fractions in [3/4,1]."""

from ..twentyfive.primes import (
    score,
    yields,
    ARCHIVE,
    base,
    LENGTH,
    build,
    TemporaryDirectory,
    Path,
    check_output,
)
from time import perf_counter
from .common import get, XXIV


def sweep(a):
    bs = [base(a["degree"], a["start"] + i) for i in range(LENGTH)]
    charges = {v: (c, h) for v, c, h in a["prices"]}
    hi = a["limit"]
    lo = hi * 3 // 4
    events = {lo: [], hi: []}
    keys = []
    checks = score(a)
    for name, r in a["selected"].items():
        cs = r["constants"]
        for j, seq in enumerate(
            (
                [b + c for b in bs for c in cs],
                [b + c for b in bs for c in reversed(cs)],
                [b + c for c in cs for b in bs],
            )
        ):
            paid = hits = 0
            k = (name, j)
            for x in seq:
                d, h = charges[x]
                paid += d
                hits += h
                if paid <= hi:
                    events.setdefault(max(paid, lo), []).append((len(keys), h))
            assert (paid, hits) == (r["divisions"], r["hits"])
            keys.append(k)
    total = [0] * len(keys)
    worst = [-1] * len(keys)
    first = [0] * len(keys)
    area = [0] * len(keys)
    points = sorted(events)
    trace = []
    for i, c in enumerate(points):
        for k, h in events[c]:
            total[k] += h
        if not trace or total != trace[-1][1]:
            trace.append((c, total[:]))
        oracle = max(total)
        for k, v in enumerate(total):
            if oracle - v > worst[k]:
                worst[k] = oracle - v
                first[k] = c
            area[k] += (oracle - v) * ((points[i + 1] if c < hi else hi) - c)
    for j, k in enumerate(keys):
        for q, p in zip([6, 7, 8], checks[k][0]):
            assert next(t[j] for c, t in reversed(trace) if c <= hi * q // 8) == p[0]
    return dict(
        keys=keys,
        limit=hi,
        worst=worst,
        area=area,
        first=first,
        events=len(points),
        trace=trace,
        grid=list(checks.items()),
    )


def run(times, inputs):
    started = perf_counter()
    train = [sweep(a) for a in get("primes", XXIV)]
    frozen = {}
    for d in (4, 5):
        x = [r for r, a in zip(train, get("primes", XXIV)) if a["degree"] == d]
        assert x[0]["keys"] == x[1]["keys"]
        costs = [
            (max(v), sum(w), i)
            for i, (v, w) in enumerate(
                zip(zip(*(r["worst"] for r in x)), zip(*(r["area"] for r in x)))
            )
        ]
        frozen[d] = x[0]["keys"][min(costs)[2]]
    times["train"] = perf_counter() - started
    old = get("primes")["windows"]
    data = yields(
        times, inputs, archive=ARCHIVE, frozen_start=1136, starts=(1360, 1392)
    )
    with TemporaryDirectory() as dirname:
        exe = build(dirname, "equal_work", Path(__file__).parents[1] / "twentytwo")
        for a in data:
            t = perf_counter()
            d = a["degree"]
            a["limit"] = {4: 9000000, 5: 200000000}[d]
            vals = sorted(
                {
                    base(d, a["start"] + i) + c
                    for i in range(LENGTH)
                    for r in a["selected"].values()
                    for c in r["constants"]
                }
            )
            raw = check_output([exe], input=" ".join(map(str, vals)), text=True)
            a["prices"] = [
                [v, *map(int, line.split())]
                for v, line in zip(vals, raw.splitlines(), strict=True)
            ]
            times[f"ledger{d}/{a['start']}"] = perf_counter() - t
    results = []
    for a in old + data:
        r = sweep(a)
        i = r["keys"].index(frozen[a["degree"]])
        results.append(dict(start=a["start"], degree=a["degree"], policy=i, **r))
    return dict(frozen=frozen, train=train, fresh=data, results=results)
