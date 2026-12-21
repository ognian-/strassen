"""Frozen candidate prices for the two fresh windows."""

from time import perf_counter

from ..twentyfive.primes import (
    ARCHIVE,
    LENGTH,
    Path,
    TemporaryDirectory,
    base,
    build,
    check_output,
    yields,
)


def run(times, inputs):
    data = yields(
        times, inputs, archive=ARCHIVE, frozen_start=1136, starts=(1552, 1584)
    )
    with TemporaryDirectory() as dirname:
        exe = build(dirname, "equal_work", Path(__file__).parents[1] / "twentytwo")
        for a in data:
            t = perf_counter()
            d = a["degree"]
            a["limit"] = {4: 9000000, 5: 200000000}[d]
            vals = sorted(
                {
                    base(d, a["start"] + i) + c
                    for i in range(LENGTH)
                    for r in a["selected"].values()
                    for c in r["constants"]
                }
            )
            raw = check_output([exe], input=" ".join(map(str, vals)), text=True)
            a["prices"] = [
                [v, *map(int, line.split())]
                for v, line in zip(vals, raw.splitlines(), strict=True)
            ]
            times[f"ledger{d}/{a['start']}"] = perf_counter() - t
    return data
