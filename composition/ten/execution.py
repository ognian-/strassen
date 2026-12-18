"""Frozen constraint order and training on nested subsamples of Campaign IX."""

import json
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from math import ceil
from random import Random
from statistics import median
from string import ascii_lowercase
from time import perf_counter

from ..campaign9 import ARCHIVE
from ..eight import execution as e
from ..geometry import indices
from ..nine.execution import batches
from ..residuals import constraints, graph, replay
from ..six import transfer as t

FROZEN = (7, 3, 4, 10, 0, 1, 2, 5, 6, 8, 9, 11, 12, 13)
_program = lru_cache(maxsize=1)(graph)


def frozen(env):
    """Run the IX order on a dictionary of the 26 integer inputs."""
    g, roots, _ = _program()
    return replay(g, roots, env, FROZEN)


def train(g, roots, rows, table):
    envs = [dict(zip(ascii_lowercase, r)) for r in rows]
    prices, peak = e.charge(g, envs, table)
    if peak > max(table["widths"]):
        raise ArithmeticError("clipped operand")
    work = [g.support[r] | (1 << (len(g.nodes) + j)) for j, r in enumerate(roots)]
    masks = [0] * len(roots)
    for i, env in enumerate(envs):
        v = g.run(env)
        for j, r in enumerate(roots):
            if v[r]:
                masks[j] |= 1 << i
    return greedy((masks, work, prices))


def greedy(batch):
    """Visit only the prefixes actually selected, with IX's tie rule."""
    masks, work, prices = batch
    used = 0
    survivors = (1 << len(prices)) - 1
    order = []
    while len(order) < len(work):

        def ratio(j):
            fresh = list(indices(work[j] & ~used))
            cost = sum(prices[i][q] for i in indices(survivors) for q in fresh)
            return Fraction((masks[j] & survivors).bit_count(), cost or 1), -j

        j = max((k for k in range(len(work)) if k not in order), key=ratio)
        order.append(j)
        survivors &= ~masks[j]
        used |= work[j]
    return tuple(order)


def heldout():
    seen = set()
    for r in (
        json.loads((e.SIX / "transfer.json").read_text())
        + json.loads((e.SEVEN / "execution.json").read_text())["transfer"]
    ):
        seen.update(t.population(r["seed"], r["width"], exclude=seen))
    for _, _, rows in e.batches():
        seen.update(rows)
    for _, _, rows in batches():
        seen.update(rows)
    if len(seen) != 2208:
        raise ArithmeticError("prior batches")
    for seed, width in enumerate((256, 512, 2048, 4096), 1001):
        rows = t.population(seed, width, n=64, exclude=seen)
        seen.update(rows)
        yield seed, width, rows


def run(times, inputs):
    table = json.loads((ARCHIVE / "calibration.json").read_text())
    old = json.loads((ARCHIVE / "execution.json").read_text())[0]
    if list(FROZEN) != old["orders"]["greedy"]:
        raise ArithmeticError("frozen schedule")
    g, roots, _ = graph()
    orders = {"printed": t.RAW, "frozen": FROZEN}
    source = list(batches())[:3]
    samples = defaultdict(list)
    rng = Random(1000)
    sizes = [1, 4, 16, 64]
    training = {3 * k: [r for _, _, batch in source for r in batch[:k]] for k in sizes}
    for rep in range(10):
        keys = list(training)
        rng.shuffle(keys)
        for n in keys:
            start = perf_counter()
            order = train(g, roots, training[n], table)
            elapsed = perf_counter() - start
            if rep:
                samples[n].append(elapsed)
            if orders.setdefault(str(n), order) != order:
                raise ArithmeticError("training")
    for n, rows in training.items():
        masks, work, _ = t.compile_batch(g, roots, rows)
        cost, _ = e.charge(g, [dict(zip(ascii_lowercase, r)) for r in rows], table)
        if orders[str(n)] != t.optimize((masks, work, cost), "greedy", True)["order"]:
            raise ArithmeticError("greedy")
    if orders["192"] != FROZEN:
        raise ArithmeticError("IX")
    planning = {k: 0 if k in ("printed", "frozen") else median(samples[int(k)]) for k in orders}
    totals = defaultdict(float)
    result = []
    for seed, width, rows in heldout():
        envs = [dict(zip(ascii_lowercase, row)) for row in rows]
        masks, work, _ = t.compile_batch(g, roots, rows)
        paid, peak = e.charge(g, envs, table)
        if peak > max(table["widths"]):
            raise ArithmeticError("clipped operand")
        expected = [not any(constraints(row)) for row in rows]
        costs = {}
        for k, order in orders.items():
            runs = [t.lazy(g, roots, r, order) for r in rows]
            if [x[0] for x in runs] != expected:
                raise ArithmeticError("predicate")
            costs[k] = dict(
                zip(("hits", "tests", "nodes", "width"), map(sum, zip(*runs))),
                ns=e.price_order((masks, work, paid), order),
            )
        raw = defaultdict(list)
        for rep in range(16):
            distinct = list(dict.fromkeys(orders.values()))
            rng.shuffle(distinct)
            for order in distinct:
                start = perf_counter()
                values = [replay(g, roots, env, order) for env in envs]
                elapsed = perf_counter() - start
                if [x for x, c in values] != expected:
                    raise ArithmeticError("verdict")
                if any(
                    sum(c for x, c in values) != costs[key]["nodes"]
                    for key, o in orders.items()
                    if order == o
                ):
                    raise ArithmeticError("trace")
                if rep:
                    raw[order].append(elapsed)
        times[seed] = {k: median(raw[o]) for k, o in orders.items()}
        for k in orders:
            totals[k] += times[seed][k]
        result.append(dict(seed=seed, width=width, n=len(rows), peak=peak, costs=costs))

    def payback(k, base):
        saving = totals[base] - totals[k]
        return max(1, ceil(planning[k] / saving)) if saving > 0 else None

    times["summary"] = {
        k: [planning[k], totals[k], payback(k, "printed"), payback(k, "frozen")] for k in orders
    }
    return dict(orders=orders, batches=result)
