"""Freeze the scaled, adjacent and translated ordinate panels before scoring."""

from time import perf_counter

import mpmath as mp
import numpy as np

from ..fiftyfive.ulamfreq import frequencies

BANDS = ((5632, 5887), (6400, 6655))
NAMES = ("zero", "quarter", "mid", "threequarter", "next", "translated", "linear")


def run(times, inputs):
    result = {}
    with mp.workdps(30):
        result["fixed"] = frequencies(list(range(1, 9)))
        for a, b in BANDS:
            stamp = perf_counter()
            threshold = [mp.pi * j * (a + b) / 8 for j in range(1, 9)]
            ids = [int(mp.nzeros(x)) + 1 for x in threshold]
            entry = frequencies(ids)
            assert all(
                x < mp.mpf(y)
                for x, y in zip(threshold, entry["panels"]["zero"], strict=True)
            )
            result[str(a)] = entry
            times[str(a)] = perf_counter() - stamp
        for row in result.values():
            values = row["panels"]
            values["next"] = [row["roots"][j + 1] for j in row["indices"]]
            values["translated"] = [
                mp.nstr(mp.mpf(x) + mp.mpf("0.01"), 23) for x in values["zero"]
            ]
    result["hidden"] = (
        np.random.Generator(np.random.PCG64(570057)).permutation(len(NAMES)).tolist()
    )
    return result
