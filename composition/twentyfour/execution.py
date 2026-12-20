"""Replay the schedules learned in XXIII on unequal dwell streams."""

from itertools import product
from random import Random
from string import ascii_lowercase
from time import perf_counter

from ..twentythree.execution import accept, evaluate, population, x
from .common import get


def stream(seed, before, during, width, graph, roots, table, seen, timing):
    rng = Random(seed)
    first, second = (
        (2 + seed % 4, 17 + seed % 6)
        if (seed // 2) % 2
        else (7 + seed % 5, 10 + seed % 5)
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
    streams = []
    seen = set()
    for j, ((a, b), w) in enumerate(list(product(menus, [256, 1024])) * 2):
        seed = 24001 + j
        streams.append(
            stream(seed, a, b, w, g, roots, table, seen, times.setdefault(seed, {}))
        )
    policies = {
        k: v
        for k, v in get("execution")["policies"].items()
        if k in ["lag9", "lag0", "1", "6", "9", "24", "fixed"]
    }
    assert len(policies) == 7
    results = {
        k: [
            evaluate(r, s)
            + [
                sum(
                    not any(t <= i < u for i in s)
                    for t, u in zip(r["switches"], r["switches"][1:] + [24])
                )
            ]
            for r in streams
        ]
        for k, s in policies.items()
    }
    holdout = {k: list(map(sum, zip(*z))) for k, z in results.items()}
    return dict(
        streams=streams,
        policies=policies,
        results=results,
        holdout=holdout,
        tuples=len(seen),
    )
