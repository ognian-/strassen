"""Hold the two periods six and nine fixed over twelve new streams."""

from ..campaign20 import ARCHIVE
from ..seventeen.execution import old, price


def primes(times, inputs):
    return old.yields(times, inputs, archive=ARCHIVE, frozen_start=1008, starts=(1040, 1072))


def run(times, inputs):
    chosen = (6, 9)
    switches = (16, 6, 12, 9, 14, 11, 13, 17, 8, 15, 7, 10)
    fresh = old.previous.run(times, inputs, start_seed=21001, switches=switches)
    for r, s in zip(fresh, switches, strict=True):
        r.update(switch=s, prices=[price(r, (i, i))[0] for i in range(1, 25)])
        if [r["prices"][-1], r["prices"][0]] != r["nodes"][1:]:
            raise ArithmeticError("segment")
    totals = list(map(sum, zip(*(r["prices"] for r in fresh))))
    return dict(
        chosen=chosen,
        streams=fresh,
        totals=totals,
        scores=[totals[k - 1] for k in chosen],
        delta=[r["prices"][5] - r["prices"][8] for r in fresh],
    )
