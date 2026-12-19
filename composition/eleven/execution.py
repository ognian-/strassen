"""Price retraining on controlled mixture shifts and check forward yield."""

import json
from collections import defaultdict
from math import ceil
from random import Random
from statistics import median
from string import ascii_lowercase
from time import perf_counter

from ..campaign10 import ARCHIVE
from ..nine.primes import run as yields
from ..ten import execution as x


def primes(times, inputs):
    return yields(times, inputs, archive=ARCHIVE, frozen_start=368, starts=(400, 432))


def population(rng, mixture, width):
    if mixture == "late":
        # Preserve the first ten residuals of the large near solution.
        a = dict(zip(ascii_lowercase, x.t.almost(False)))
        a[rng.choice("bst")] += 1 + rng.getrandbits(width)
    else:
        a = {k: rng.getrandbits(width) for k in ascii_lowercase}
        if mixture == "shift":
            a["y"] = a["n"] + a["l"] + a["v"]
            a["e"] = 2 * a["n"] + a["p"] + a["q"] + a["z"]
        elif mixture == "mixed":
            return population(rng, rng.choice(("late", "box", "shift")), width)
    return tuple(a[k] for k in ascii_lowercase)


def run(times, inputs):
    table = json.loads((x.ARCHIVE / "calibration.json").read_text())
    g, roots, _ = x.graph()
    seen = set()
    rows = []
    for group in ("box", "shift", "late", "mixed"):
        for split in range(6):
            width = (256, 1024)[split % 2]
            seed = 1101 + len(rows)
            rng = Random(seed)
            data = [population(rng, group, width) for _ in range(80)]
            if set(data) & seen or len(set(data)) != len(data):
                raise ArithmeticError("overlap")
            seen.update(data)
            training, test = data[:16], data[16:]
            orders = {"frozen": x.FROZEN}
            plans = {}
            for n in (2, 8, 16):
                samples = []
                for _ in range(3):
                    start = perf_counter()
                    v = x.train(g, roots, training[:n], table)
                    samples.append(perf_counter() - start)
                    if orders.setdefault(str(n), v) != v:
                        raise ArithmeticError("order")
                plans[str(n)] = median(samples)
            envs = [dict(zip(ascii_lowercase, v)) for v in test]
            masks, work, _ = x.t.compile_batch(g, roots, test)
            prices, peak = x.e.charge(g, envs, table)
            if peak > max(table["widths"]):
                raise ArithmeticError("clipped")
            truth = [not any(x.constraints(v)) for v in test]
            costs = {}
            for key, order in orders.items():
                direct = [x.t.lazy(g, roots, row, order) for row in test]
                if [d[0] for d in direct] != truth:
                    raise ArithmeticError("validation")
                costs[key] = dict(
                    nodes=sum(d[2] for d in direct),
                    charge=x.e.price_order((masks, work, prices), order),
                )
            raw = defaultdict(list)
            for rep in range(16):
                distinct = list(dict.fromkeys(orders.values()))
                rng.shuffle(distinct)
                for order in distinct:
                    start = perf_counter()
                    values = [x.replay(g, roots, env, order) for env in envs]
                    elapsed = perf_counter() - start
                    if [v for v, _ in values] != truth or any(
                        sum(n for _, n in values) != costs[k]["nodes"]
                        for k, o in orders.items()
                        if order == o
                    ):
                        raise ArithmeticError("replay")
                    if rep:
                        raw[order].append(elapsed)
            replay = {k: median(raw[o]) for k, o in orders.items()}
            savings = {k: replay["frozen"] - replay[k] for k in plans}
            payback = {k: ceil(plans[k] / s) if s > 0 else None for k, s in savings.items()}
            times[seed] = dict(training=plans, replay=replay, payback=payback)
            rows.append(
                dict(
                    group=group,
                    split=split,
                    width=width,
                    seed=seed,
                    n=len(test),
                    peak=peak,
                    hits=sum(truth),
                    orders=orders,
                    costs=costs,
                )
            )
    return rows
