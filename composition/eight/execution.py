"""Calibrated weighted Walsh scores for simultaneous constraint schedules."""

import json
from bisect import bisect_left
from collections import Counter, defaultdict
from random import Random
from statistics import median
from string import ascii_lowercase
from time import perf_counter

from ..campaign6 import ARCHIVE as SIX
from ..campaign7 import ARCHIVE as SEVEN
from ..geometry import indices
from ..parsimony import walsh
from ..residuals import constraints, graph, replay
from ..six import transfer as t
from ..six.yields import timeit


def batches():
    old = (
        json.loads((SIX / "transfer.json").read_text())
        + json.loads((SEVEN / "execution.json").read_text())["transfer"]
    )
    seen = set()
    for r in old:
        seen.update(t.population(r["seed"], r["width"], exclude=seen))
    if len(seen) != 1280:
        raise ArithmeticError("prior batches")
    for seed, width in ((801, 8), (802, 8), (803, 64), (804, 256), (805, 1024)):
        rows = t.population(seed, width, n=96, exclude=seen)
        seen.update(rows)
        yield seed, width, rows


def charge(g, envs, table):
    widths = table["widths"]
    ns = {(op, i, j): v for op, i, j, v in table["ns"]}
    result = []
    peak = 0
    for env in envs:
        vals = g.run(env)
        costs = []
        for op, *args in g.nodes:
            if op == "load":
                costs.append(ns[op, 0, 0])
            else:
                x, y = sorted((abs(vals[i]).bit_length() for i in args), reverse=True)
                peak = max(peak, x)
                a, b = (min(len(widths) - 1, bisect_left(widths, k)) for k in (x, y))
                costs.append(ns[op, a, b])
        result.append(costs + [ns["test", 0, 0]] * 14)
    return result, peak


def zeta(v):
    out = list(v)
    jump = 1
    while jump < len(out):
        for i in range(0, len(out), 2 * jump):
            for j in range(i, i + jump):
                out[j + jump] += out[j]
        jump *= 2
    return out


def survivor(v):
    """Sum prices over patterns with no failures in a chosen prefix."""
    sums = zeta(walsh(v))
    return [x >> i.bit_count() for i, x in enumerate(sums)]


def groups(batch):
    masks, work, prices = batch
    failures = [sum(((m >> i) & 1) << j for j, m in enumerate(masks)) for i in range(len(prices))]
    owners = defaultdict(list)
    for u in range(len(prices[0])):
        mask = sum((w >> u & 1) << j for j, w in enumerate(work))
        if mask:
            owners[mask].append(u)
    hist = {}
    for mask, items in owners.items():
        v = [0] * (1 << len(masks))
        for f, p in zip(failures, prices):
            v[f] += sum(p[u] for u in items)
        hist[mask] = v
    return hist


def spectral(batch, timer):
    m = len(batch[0])
    hist = timeit(timer, "group", lambda: groups(batch))
    spectra = timeit(timer, "walsh", lambda: {k: survivor(v) for k, v in hist.items()})
    direct = timeit(timer, "zeta", lambda: {k: zeta(v)[::-1] for k, v in hist.items()})
    if direct != spectra:
        raise ArithmeticError("transform")
    owners = [[k for k in hist if k >> j & 1] for j in range(m)]

    def dp():
        rows = [(0, ())]
        for s in range(1, 1 << m):

            def step(j):
                prev = s ^ (1 << j)
                c, order = rows[prev]
                extra = sum(spectra[k][prev] for k in owners[j] if not prev & k)
                return c + extra, order + (j,)

            rows.append(min(map(step, indices(s))))
        return rows[-1]

    cost, order = timeit(timer, "spectral_dp", dp)
    return dict(order=order, cost=cost, groups=len(hist), coefficients=len(hist) * (1 << m))


def price_order(batch, order):
    masks, work, prices = batch
    total = 0
    for i, row in enumerate(prices):
        used = 0
        for j in order:
            total += sum(row[q] for q in indices(work[j] & ~used))
            used |= work[j]
            if masks[j] >> i & 1:
                break
    return total


def run(inputs, times):
    table = json.loads((inputs / "calibration.json").read_text())
    g, roots, _ = graph()
    report = []
    frozen = {}
    for seed, width, rows in batches():
        timer = Counter()
        envs = [dict(zip(ascii_lowercase, row)) for row in rows]
        batch = timeit(timer, "profile", lambda: t.compile_batch(g, roots, rows))
        prices, peak = timeit(timer, "pricing", lambda: charge(g, envs, table))
        paid = (*batch[:2], prices)
        model = spectral(paid, timer)
        direct = timeit(timer, "direct_dp", lambda: t.optimize(paid, "width"))
        if model["order"] != direct["order"] or model["cost"] != direct["cost"]:
            raise ArithmeticError("planner")
        orders = dict(printed=t.RAW, **frozen, calibrated=model["order"])
        for name in ("width", "nodes", "greedy"):
            orders[name] = timeit(
                timer,
                "plan_" + name,
                lambda: t.optimize(paid if name == "greedy" else batch, name, name == "greedy")[
                    "order"
                ],
            )
        if not frozen:
            frozen = {"frozen_" + k: orders[k] for k in ("calibrated", "nodes", "width")}
        expected = [not any(constraints(row)) for row in rows]
        costs = {}
        for name, order in orders.items():
            runs = [t.lazy(g, roots, r, order) for r in rows]
            if [r[0] for r in runs] != expected:
                raise ArithmeticError("predicate")
            costs[name] = dict(
                zip(("hits", "tests", "nodes", "width"), map(sum, zip(*runs))),
                ns=price_order(paid, order),
            )
        if min(c["ns"] for c in costs.values()) != model["cost"]:
            raise ArithmeticError("price")
        samples = defaultdict(list)
        rng = Random(seed)
        for rep in range(11):
            for name in rng.sample(list(orders), len(orders)):
                order = orders[name]
                start = perf_counter()
                values = [replay(g, roots, e, order) for e in envs]
                elapsed = perf_counter() - start
                if [x for x, c in values] != expected or sum(c for x, c in values) != costs[name][
                    "nodes"
                ]:
                    raise ArithmeticError("lazy")
                if rep:
                    samples[name].append(elapsed)
        for name, v in samples.items():
            timer["replay_" + name] = median(v)
        times[seed] = timer
        report.append(
            dict(
                seed=seed,
                width=width,
                n=len(rows),
                peak=peak,
                model=model,
                orders=orders,
                costs=costs,
            )
        )
    return report
