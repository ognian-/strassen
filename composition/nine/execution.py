"""Train once on three widths and charge both fixed and adaptive schedules."""

import json
from collections import Counter, defaultdict
from random import Random
from statistics import median
from string import ascii_lowercase
from time import perf_counter

from ..eight import execution as e
from ..eight.pricing import measure
from ..residuals import constraints, graph, replay
from ..six import transfer as t
from ..six.yields import timeit


def calibration(times, inputs):
    widths = (8, 64, 256, 1024, 4096, 16384, 32768, 65536, 131072)
    ns = []
    for op in ("load", "test", "+", "-", "*"):
        for i, x in enumerate(widths):
            for j, y in enumerate(widths[: i + 1]):
                if op in ("load", "test") and (i or j):
                    continue
                ns.append((op, i, j, measure(op, (1 << x) - 3, (1 << y) - 5)))
    return dict(widths=widths, ns=ns)


def batches():
    seen = set()
    for r in (
        json.loads((e.SIX / "transfer.json").read_text())
        + json.loads((e.SEVEN / "execution.json").read_text())["transfer"]
    ):
        seen.update(t.population(r["seed"], r["width"], exclude=seen))
    for _, _, rows in e.batches():
        seen.update(rows)
    if len(seen) != 1760:
        raise ArithmeticError("prior batches")
    for seed, width in enumerate((64, 1024, 2048, 128, 768, 1536, 4096), 901):
        rows = t.population(seed, width, n=64, exclude=seen)
        seen.update(rows)
        yield seed, width, rows


def run(times, inputs):
    table = json.loads((inputs / "calibration.json").read_text())
    g, roots, _ = graph()
    batches9 = list(batches())
    train = [x for _, _, rows in batches9[:3] for x in rows]
    frozen = {}
    report = []
    for seed, width, rows in [(900, [w for _, w, _ in batches9[:3]], train), *batches9[3:]]:
        timer = Counter()
        envs = [dict(zip(ascii_lowercase, row)) for row in rows]
        batch = timeit(timer, "profile", lambda: t.compile_batch(g, roots, rows))
        prices, peak = timeit(timer, "pricing", lambda: e.charge(g, envs, table))
        if peak > max(table["widths"]):
            raise ArithmeticError("clipped operand")
        paid = (*batch[:2], prices)
        model = e.spectral(paid, timer)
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
        if seed == 900:
            frozen = {"fixed_" + k: orders[k] for k in ("calibrated", "nodes", "width", "greedy")}
        expected = [not any(constraints(row)) for row in rows]
        costs = {}
        for name, order in orders.items():
            runs = [t.lazy(g, roots, r, order) for r in rows]
            if [r[0] for r in runs] != expected:
                raise ArithmeticError("predicate")
            costs[name] = dict(
                zip(("hits", "tests", "nodes", "width"), map(sum, zip(*runs))),
                ns=e.price_order(paid, order),
            )
        if min(c["ns"] for c in costs.values()) != model["cost"]:
            raise ArithmeticError("cost")
        rng = Random(seed)
        samples = defaultdict(list)
        # One timing per distinct schedule within a batch.
        for rep in range(10):
            distinct = list(dict.fromkeys(orders.values()))
            rng.shuffle(distinct)
            for order in distinct:
                start = perf_counter()
                values = [replay(g, roots, env, order) for env in envs]
                elapsed = perf_counter() - start
                if [x for x, c in values] != expected:
                    raise ArithmeticError("replay")
                if any(
                    sum(c for x, c in values) != costs[name]["nodes"]
                    for name, o in orders.items()
                    if order == o
                ):
                    raise ArithmeticError("nodes")
                if rep:
                    samples[order].append(elapsed)
        for name, o in orders.items():
            timer["replay_" + name] = median(samples[o])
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

    # Include the one-off training charge for each fixed method. Profile
    # every batch when adapting, even if the derived order happens to tie.
    def planner(name, timer):
        if name == "printed":
            return 0
        total = timer["profile"]
        if name in ("greedy", "calibrated", "zeta", "walsh"):
            total += timer["pricing"]
        if name in ("walsh", "zeta"):
            return total + timer["group"] + timer[name] + timer["spectral_dp"]
        return total + timer["direct_dp" if name == "calibrated" else "plan_" + name]

    billed = {}
    for name in [*orders, "walsh", "zeta"]:
        method = name.removeprefix("fixed_")
        policy = "calibrated" if name in ("walsh", "zeta") else name
        cost = sum(
            planner(method, times[j])
            for j in ([900] if name.startswith("fixed_") else range(904, 908))
        )
        seconds = sum(times[j]["replay_" + policy] for j in range(904, 908))
        billed[name] = [cost, seconds, cost + seconds]
    times["planning_replay_total"] = billed
    return report
