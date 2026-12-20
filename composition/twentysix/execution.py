"""Segment costs for lost regimes and cold probes on unequal dwells."""

from itertools import product
from random import Random
from string import ascii_lowercase
from time import perf_counter

from ..twentythree.execution import accept, evaluate, population, x
from .common import get


def stream(seed, before, during, width, graph, roots, table, seen, timing):
    rng = Random(seed)
    first, second = (
        (1 + seed % 6, 16 + seed % 8)
        if (seed // 2) % 2
        else (6 + seed % 6, 8 + seed % 6)
    )

    def draw(group, n):
        data = [population(rng, group, width) for _ in range(n)]
        assert len(set(data)) == n and not seen.intersection(data)
        seen.update(data)
        return data

    sample = draw(before, 16)
    t = perf_counter()
    order = x.train(graph, roots, sample, table)
    timing["train"] = perf_counter() - t
    timing["batches"] = []
    rows = []
    for j in range(24):
        z = []
        dt = []
        for n in [4, 64]:
            data = draw(during if first <= j < second else before, n)
            envs = [dict(zip(ascii_lowercase, row)) for row in data]
            truth = [not any(x.constraints(row)) for row in data]
            for plan in (x.FROZEN, order):
                t = perf_counter()
                ans = [x.replay(graph, roots, e, plan) for e in envs]
                dt.append(perf_counter() - t)
                assert [v for v, _ in ans] == truth
                z.append(sum(cost for _, cost in ans))
        rows.append([*z, accept(*z[:2])])
        timing["batches"].append(dt)
    return dict(
        seed=seed,
        width=width,
        groups=[before, during, before],
        order=order,
        training=16 * (2 * len(graph.nodes) + len(roots)),
        switches=[first, second],
        batches=rows,
    )


def run(times, inputs):
    table = get("calibration", x.ARCHIVE)
    g, roots, _ = x.graph()
    menus = [
        ("late", "box"),
        ("shift", "box"),
        ("box", "late"),
        ("shift", "late"),
        ("late", "mixed"),
        ("mixed", "shift"),
    ]
    policies = get("execution")["policies"]
    baseline = get("execution")["holdout"]
    fits = {}
    for loss, warm in [(0, 0), (1, 0), (1, 1), (1, 4)]:
        key = f"protected/{loss}/{warm}"
        fits[key] = fit(get("execution")["streams"], loss, warm)
        policies[key] = fits[key][1]
    streams = []
    seen = set()
    for j, ((a, b), w) in enumerate(list(product(menus, [256, 1024])) * 2):
        seed = 26001 + j
        streams.append(
            stream(seed, a, b, w, g, roots, table, seen, times.setdefault(seed, {}))
        )
    results = {k: [bill(r, s) for r in streams] for k, s in policies.items()}
    holdout = {k: list(map(sum, zip(*z))) for k, z in results.items()}
    # Rebuild from the identical calibration population at each actual eviction.
    for r in streams:
        rng = Random(r["seed"])
        sample = [population(rng, r["groups"][0], r["width"]) for _ in range(16)]
        sec = times[r["seed"]]["rebuilds"] = {}
        for name, s in policies.items():
            sec[name] = []
            for i, j in zip(s, s[1:]):
                if j > i + 1:
                    start = perf_counter()
                    assert x.train(g, roots, sample, table) == r["order"]
                    sec[name].append(perf_counter() - start)
    return dict(
        baseline=baseline,
        streams=streams,
        policies=policies,
        results=results,
        holdout=holdout,
        tuples=len(seen),
        fits=fits,
    )


def bill(r, s):
    value = evaluate(r, s)
    missed = [
        (i, j)
        for i, j in zip(r["switches"], r["switches"][1:] + [24])
        if not any(i <= x < j for x in s)
    ]
    lost = sum(row[2] for i, j in missed for row in r["batches"][i:j])
    evicted = sum(j > i + 1 for i, j in zip(s, s[1:]))
    return value + [len(missed), lost, evicted, r["training"] * evicted]


def fit(streams, loss, warm):
    def price(r, i, j):
        rows = r["batches"]
        probes = sum(rows[i][:2]) if i >= 0 else 0
        work = sum(t[3 if i >= 0 and rows[i][-1] else 2] for t in rows[max(i, 0) : j])
        lost = sum(
            row[2]
            for a, b in zip(r["switches"], r["switches"][1:] + [24])
            if i < a and b <= j
            for row in rows[a:b]
        )
        return (
            work
            + probes
            + loss * lost
            + warm * r["training"] * (0 <= i < j - 1 and j < 24)
        )

    dp = {-1: (sum(r["training"] for r in streams), [])}
    for j in range(25):
        dp[j] = min(
            (cost + sum(price(r, i, j) for r in streams), s + ([j] if j < 24 else []))
            for i, (cost, s) in dp.items()
            if j != 24 or i == 23
        )
    cost, s = dp[24]
    assert cost == sum(
        t[0] + loss * t[-3] + warm * t[-1] for t in (bill(r, s) for r in streams)
    )
    return [cost, s]
