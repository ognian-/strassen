"""Blinded low and band-scaled frequency sets for the registered LV Ulam trial."""

import json
from time import perf_counter

import mpmath as mp
import numpy as np

BANDS = ((2048, 2303), (3072, 3327))
NAMES = ("zero", "quarter", "mid", "threequarter", "linear")


def frequencies(ids):
    roots = {}
    for i in sorted(set(ids) | {j + 1 for j in ids}):
        x = mp.zetazero(i)
        assert abs(mp.re(x) - mp.mpf(".5")) < mp.mpf("1e-25") and abs(
            mp.zeta(x)
        ) < mp.mpf("1e-22")
        roots[i] = mp.im(x)
    a = [roots[j] for j in ids]
    sets = [
        [x + (roots[j + 1] - x) * q / 4 for x, j in zip(a, ids, strict=True)]
        for q in range(4)
    ]
    sets.append([a[0] + (a[-1] - a[0]) * q / 7 for q in range(8)])
    return {
        "indices": ids,
        "roots": {i: mp.nstr(x, 25) for i, x in roots.items()},
        "panels": {
            name: [mp.nstr(y, 25) for y in v]
            for name, v in zip(NAMES, sets, strict=True)
        },
    }


def read(inputs):
    return json.loads((inputs / "ulamfreq.json").read_text())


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
    rng = np.random.Generator(np.random.PCG64(550055))
    result["hidden"] = [rng.permutation(4).tolist() for _ in range(8)]
    return result
