"""Reprice signed output pairs and triples before applying the XVII envelope screen."""

import json
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import combinations, product
from ..six.overlap import solve
from ..seventeen import compiler as prev
from ..sixteen.compiler import ARCHIVE, library, orient
from ..shared import Circuit


@lru_cache(None)
def alphabet(n):
    return tuple(
        tuple((1, *sign)[s.index(j)] if j in s else 0 for j in range(n))
        for k in (2, 3)
        for s in combinations(range(n), k)
        for sign in product((1, -1), repeat=k - 1)
    )


def price(rows):
    return solve(rows, cap=1000000, extra=alphabet(len(rows[0])))


@lru_cache(None)
def output(rows):
    r = price(rows)
    adj = Circuit(0, r["gates"], r["outputs"]).transpose(len(rows[0]))
    if r["reversed"] != len(adj.gates) or r["reversed"] != len(r["gates"]) + len(rows) - len(
        rows[0]
    ):
        raise ArithmeticError("reversal")
    return dict(gates=adj.gates, outputs=adj.outputs)


def compare(job):
    rows, old = job
    r = price(rows)
    return old - r["reversed"], r["states"]


def run(times, inputs):
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    hosts, _ = library()
    tasks = {}
    bounded = 0
    for i, (h, cert) in enumerate(zip(hosts, panel["certificates"], strict=True)):
        costs = [r[-1] for r in panel["baseline"]]
        for on, off, v in cert["cubes"]:
            for m in range(1, 512):
                if m & on == on and not m & off:
                    costs[m - 1] += v[-1]
        for m, cost in enumerate(costs, 1):
            _, rows = prev.targets(h, m, [], [])
            lower = (
                len({orient(w) for w in rows if sum(map(abs, w)) > 1}) + len(rows) - m.bit_count()
            )
            if lower > cost:
                raise ArithmeticError("cost")
            if lower == cost:
                bounded += 1
                continue
            tasks.setdefault((rows, cost), []).append((i, m))
    with ProcessPoolExecutor(5) as pool:
        results = list(pool.map(compare, tasks, chunksize=4))
    gains = [(t, g) for (g, _), ts in zip(results, tasks.values()) for t in ts if g]
    if gains:
        raise ArithmeticError(("core gains", gains[:10]))
    return dict(
        core=dict(
            bounded=bounded, unique=len(tasks), states=sum(r[1] for r in results), gains=gains
        ),
        **prev.run(times, inputs, output),
    )
