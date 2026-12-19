"""Learn bounded gaps from the outcome of the last paid probe."""

import json
from itertools import product
from ..campaign15 import ARCHIVE
from ..fifteen.execution import previous as old, segment


def primes(times, inputs):
    return old.yields(times, inputs, archive=ARCHIVE, frozen_start=688, starts=(720, 752))


def price(r, gaps):
    rows = r["batches"]
    probes = []
    cost = r["training"]
    i = 0
    while i < 24:
        probes.append(i)
        j = min(24, i + gaps[int(rows[i][-1])])
        cost += segment(rows, i, j)
        i = j
    return cost, probes


def run(times, inputs):
    panel = json.loads((ARCHIVE / "execution.json").read_text())
    train = panel["streams"]
    scores = [(sum(price(r, p)[0] for r in train), p) for p in product(range(1, 6), repeat=2)]
    best = min(scores)[1]
    adaptive = min(r for r in scores if r[1][0] != r[1][1])[1]
    fixed = min(r for r in scores if r[1][0] == r[1][1])[1]
    switches = (17, 6, 12, 8, 11, 15, 7, 10, 14, 9, 16, 13)
    fresh = old.previous.run(times, inputs, start_seed=16001, switches=switches)
    fit = panel["policies"]["fit"]
    for s, r in zip(switches, fresh, strict=True):
        r["switch"] = s
        r["costs"] = {str(i): price(r, (i, i))[0] for i in [1, 2, 3, 4, 5, 6, 12, 24]}
        r["costs"]["XV"] = r["training"] + sum(
            segment(r["batches"], i, j) for i, j in zip(fit, fit[1:] + [24])
        )
        r["costs"]["adaptive"], r["visits"] = price(r, adaptive)
        r["costs"]["policy"], r["probes"] = price(r, best)
        if [r["costs"][k] for k in ("24", "1")] != r["nodes"][1:]:
            raise ArithmeticError("charges")
    return dict(
        training=scores,
        choice=best,
        adaptive=adaptive,
        fixed=fixed,
        prior=fit,
        streams=fresh,
        totals={k: sum(r["costs"][k] for r in fresh) for k in fresh[0]["costs"]},
    )
