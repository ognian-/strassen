"""Two changes, arbitrary paid schedules, and truly prospective division budgets."""

import json
from itertools import product
from pathlib import Path
from random import Random
from string import ascii_lowercase
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign22 import ARCHIVE
from ..nine.matrix import build
from ..six.yields import LENGTH, base
from ..thirteen.execution import accept, population, x, yields


def prefix(pairs, limit):
    cost = n = h = 0
    for a, b in pairs:
        if cost + a > limit:
            return [h, n, limit - cost, cost, 0]
        cost += a
        h += b
        n += 1
    return [h, n, 0, cost, limit - cost]


def primes(times, inputs):
    data = yields(
        times, inputs, archive=ARCHIVE, frozen_start=1136, starts=(1168, 1200)
    )
    with TemporaryDirectory() as d:
        exe = build(d, "equal_work", Path(__file__).parents[1] / "twentytwo")
        for a in data:
            t = perf_counter()
            deg = a["degree"]
            limit = a["limit"] = {4: 9000000, 5: 200000000}[deg]
            bs = [base(deg, i) for i in range(a["start"], a["start"] + LENGTH)]
            vals = sorted(
                {
                    b + c
                    for b in bs
                    for r in a["selected"].values()
                    for c in r["constants"]
                }
            )
            raw = check_output([exe], input=" ".join(map(str, vals)), text=True)
            pay = dict(
                zip(
                    vals,
                    [list(map(int, l.split())) for l in raw.splitlines()],
                    strict=True,
                )
            )
            for r in a["selected"].values():
                cs = r["constants"]
                lists = [
                    [pay[b + c] for b in bs for c in cs],
                    [pay[b + c] for b in bs for c in reversed(cs)],
                    [pay[b + c] for c in cs for b in bs],
                ]
                for xs in lists:
                    assert list(map(sum, zip(*xs))) == [r["divisions"], r["hits"]]
                r["charged"] = [prefix(xs, limit) for xs in lists]
            a["prices"] = [[v, *p] for v, p in pay.items()]
            times[f"ledger{deg}/{a['start']}"] = perf_counter() - t
    return data


def stream(seed, before, during, width, graph, roots, table, seen, timing):
    rng = Random(seed)
    first, second = 4 + (seed * 5) % 7, 14 + (seed * 3) % 8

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


def segment(r, i, j):
    rows = r["batches"]
    a, b, _, _, ok = rows[i]
    nodes = a + b + sum(t[2 + int(ok)] for t in rows[i:j])
    return nodes, sum(j - s for s in r["switches"] if i < s <= j)


def fit(train):
    # At a given elapsed lag retain the cheapest prefix ending at a paid probe.
    dp = [{} for _ in range(25)]
    dp[0][0] = (sum(r["training"] for r in train), [])
    for i in range(24):
        for j in range(i + 1, 25):
            work, lag = map(sum, zip(*(segment(r, i, j) for r in train)))
            for k, (n, s) in dp[i].items():
                key = k + lag
                cand = (n + work, s + [i])
                if key not in dp[j] or dp[j][key] > cand:
                    dp[j][key] = cand
    best = float("inf")
    out = []
    for k, (n, s) in sorted(dp[24].items()):
        if n < best:
            out.append([k, n, s])
            best = n
    return out


def evaluate(r, s):
    active = False
    work = probes = 0
    for j, (a, b, c, d, ok) in enumerate(r["batches"]):
        if j in s:
            active = ok
            probes += a + b
        work += d if active else c
    delays = [next((j for j in s if j >= t), 24) - t for t in r["switches"]]
    return [r["training"] + work + probes, sum(delays), work, probes, *delays]


def run(times, inputs):
    table = json.loads((x.ARCHIVE / "calibration.json").read_text())
    g, roots, _ = x.graph()
    menus = [
        ("late", "box"),
        ("shift", "box"),
        ("box", "late"),
        ("shift", "late"),
        ("late", "mixed"),
        ("mixed", "shift"),
    ]
    streams = []
    seen = set()
    for j, ((a, b), w) in enumerate(list(product(menus, [256, 1024])) * 2):
        seed = 23001 + j
        streams.append(
            stream(seed, a, b, w, g, roots, table, seen, times.setdefault(seed, {}))
        )
    frontier = fit(streams[:12])
    policies = {str(k): list(range(0, 24, k)) for k in (1, 6, 9, 24)}
    policies["fixed"] = []
    for l, n, s in frontier:
        policies["lag" + str(l)] = s
        assert list(map(sum, zip(*(evaluate(r, s) for r in streams[:12]))))[:2] == [
            n,
            l,
        ]
    results = {k: [evaluate(r, s) for r in streams] for k, s in policies.items()}
    holdout = {k: list(map(sum, zip(*z[12:]))) for k, z in results.items()}
    return dict(
        streams=streams,
        training=frontier,
        policies=policies,
        results=results,
        holdout=holdout,
        tuples=len(seen),
    )
