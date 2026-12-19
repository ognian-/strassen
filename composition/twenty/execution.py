"""Hold the period selected in XIX fixed over twelve new streams."""

import json

from ..campaign19 import ARCHIVE
from ..seventeen.execution import old, price


def primes(times, inputs):
    return old.yields(times, inputs, archive=ARCHIVE, frozen_start=944, starts=(976, 1008))


def run(times, inputs):
    chosen = json.loads((ARCHIVE / "execution.json").read_text())["chosen"]
    switches = (8, 17, 14, 9, 11, 7, 10, 16, 6, 12, 15, 13)
    fresh = old.previous.run(times, inputs, start_seed=20001, switches=switches)
    for r, s in zip(fresh, switches, strict=True):
        r.update(switch=s, prices=[price(r, (i, i))[0] for i in range(1, 25)])
        if [r["prices"][-1], r["prices"][0]] != r["nodes"][1:]:
            raise ArithmeticError("segment")
    totals = list(map(sum, zip(*(r["prices"] for r in fresh))))
    return dict(chosen=chosen, streams=fresh, totals=totals, score=totals[chosen - 1])
