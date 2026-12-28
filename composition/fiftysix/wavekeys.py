"""Fresh masked frequency lists for the registered LVI windows."""

import json
from time import perf_counter

import mpmath as mp
import numpy as np

from ..fiftyfive.ulamfreq import frequencies

BANDS = ((4096, 4351), (5120, 5375))


def read(inputs):
    return json.loads((inputs / "wavekeys.json").read_text())


def run(times, inputs):
    result = {}
    with mp.workdps(30):
        result["fixed"] = frequencies(list(range(1, 9)))
        for a, b in BANDS:
            stamp = perf_counter()
            targets = [mp.pi * j * (a + b) / 8 for j in range(1, 9)]
            ids = [int(mp.nzeros(x)) + 1 for x in targets]
            row = frequencies(ids)
            assert all(
                x < mp.mpf(y)
                for x, y in zip(targets, row["panels"]["zero"], strict=True)
            )
            result[str(a)] = row
            times[f"scaled{a}"] = perf_counter() - stamp
        for row in result.values():
            row["panels"]["translated"] = [
                mp.nstr(mp.mpf(x) + mp.mpf("0.01"), 23) for x in row["panels"]["zero"]
            ]
    rng = np.random.Generator(np.random.PCG64(560056))
    result["hidden"] = [rng.permutation(4).tolist() for _ in range(8)]
    return result
