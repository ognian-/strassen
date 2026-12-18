"""Forward tests on disjoint data, using frozen VI, previous and current plans."""

import json
from collections import Counter
from math import isqrt
from statistics import median
from string import ascii_lowercase
from time import perf_counter

from ..campaign6 import ARCHIVE
from ..prime_search import shift
from ..residuals import constraints, graph, replay
from ..six import transfer as t
from ..six import yields as y

STARTS = (112, 144, 176)


def carry(d, panels):
    """Retain the base difference table only. Constants may change at boundaries."""
    state = list(shift(y.differences([y.base(d, x) for x in range(d + 1)]), STARTS[0]))
    total = Counter()
    for i, r in enumerate(panels):
        cs = r["selected"]["union"]["constants"]
        for x in range(r["start"], r["start"] + y.LENGTH):
            if x != STARTS[0]:
                for j in range(d):
                    state[j] += state[j + 1]
            if any(state[0] + c != y.base(d, x) + c for c in cs):
                raise ArithmeticError("carry")
        g = r["graphs"]
        for k in ("arithmetic", "eml"):
            total[k + "_restart"] += g["totals"][k]["state"]
            total[k + "_direct"] += g["totals"][k]["repeated"]
            total[k + "_carry"] += (
                (0 if i else g["init"][k]["shared"])
                + (y.LENGTH - (i == len(panels) - 1)) * g["step"][k]["shared"]
                + (g["last"][k]["shared"] if i == len(panels) - 1 else 0)
            )
    return dict(
        total,
        registers=d + 1,
        writes=d + 1 + d * (len(panels) * y.LENGTH - 1),
        outputs=len(panels) * y.LENGTH * y.BUDGET,
        final=state,
    )


def polynomials(times):
    training = json.loads((ARCHIVE / "polynomials.json").read_text())["panels"]
    out = {}
    for d in (4, 5):
        old = [r for r in training if r["degree"] == d]
        frozen, prev = [r["selected"]["union"]["constants"] for r in (old[0], old[-1])]
        panels = []
        for start in STARTS:
            timer = Counter()
            data, winner = y.panel(d, start, prev, timer)
            data["graphs"] = y.arithmetic(d, start, winner)
            xs = range(start, start + y.LENGTH)
            primes = y.sieve(isqrt(y.base(d, xs[-1]) + max(y.CONSTANTS)))
            for key, cs in (("frozen", frozen), ("rolling", prev), ("new", winner)):

                def run():
                    hits = divs = 0
                    for x in xs:
                        found, n = y.verify([y.base(d, x) + c for c in cs], primes)
                        hits += len(found)
                        divs += n
                    return hits, divs

                hits, divs = y.timeit(timer, key + "_unscreened", run)
                if hits != sum(data["scores"][(c - 1) // 2]["hits"] for c in cs):
                    raise ArithmeticError("fresh verification")
                data.setdefault("same_verifier", {})[key] = dict(
                    constants=cs, hits=hits, divisions=divs
                )
            data["planning"] = dict(
                residues_per_x=len(y.SMALL),
                mask_lookups=len(y.SMALL) * data["fixed"][1],
                ranked=data["fixed"][1],
                constants_checked=len(y.CONSTANTS),
            )
            del data["scores"]
            prev = winner
            times[f"{d}-{start}"] = timer
            panels.append(data)
        out[d] = dict(panels=panels, state=carry(d, panels))
    return out


def transfer(times):
    history = json.loads((ARCHIVE / "transfer.json").read_text())
    seen = set()
    for r in history:
        seen.update(t.population(r["seed"], r["width"], exclude=seen))
    if len(seen) != 640:
        raise ArithmeticError("training")
    g, roots, _ = graph()
    prior = history[-1]["plans"]["width"]["order"]
    out = []
    for seed, width in ((701, 4), (702, 16), (703, 64), (704, 128), (705, 4)):
        rows = t.population(seed, width, exclude=seen)
        seen.update(rows)
        timer = Counter()
        batch = y.timeit(timer, "profile", lambda: t.compile_batch(g, roots, rows))
        plans = {
            k: y.timeit(timer, "plan_" + k, lambda: t.optimize(batch, k, k == "greedy"))
            for k in ("unit", "nodes", "width", "greedy")
        }
        orders = {"printed": t.RAW, "previous": prior}
        for k in plans:
            orders["frozen_" + k] = history[0]["plans"][k]["order"]
            orders[k] = plans[k]["order"]
        prior = orders["width"]
        expected = [not any(constraints(row)) for row in rows]
        envs = [dict(zip(ascii_lowercase, row)) for row in rows]
        costs = {}
        for name, order in orders.items():
            values = [t.lazy(g, roots, row, order) for row in rows]
            total = dict(zip(("hits", "unit", "nodes", "width"), map(sum, zip(*values))))
            if [x[0] for x in values] != expected:
                raise ArithmeticError("predicate")
            if (
                name in plans
                and total["width" if name == "greedy" else name] != plans[name]["cost"]
            ):
                raise ArithmeticError("planner")

            def plain():
                return [replay(g, roots, e, order) for e in envs]

            if plain() != [(bool(a), n) for a, b, n, w in values]:
                raise ArithmeticError("replay")
            samples = []
            for _ in range(7):
                start = perf_counter()
                plain()
                samples.append(perf_counter() - start)
            timer["run_" + name] = median(samples)
            costs[name] = total
        times[seed] = timer
        out.append(
            dict(
                seed=seed,
                width=width,
                n=len(rows),
                costs=costs,
                plans=plans,
                orders=orders,
                profile_nodes=len(g.nodes) * len(rows),
            )
        )
    return out


def run(times):
    return dict(transfer=transfer(times), polynomials=polynomials(times))
