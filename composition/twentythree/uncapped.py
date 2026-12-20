"""Further full nested tests with an unlimited split-term positive control."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..thirteen.matrix import encode, variants


def select(reps):
    candidates = [i for i, r in enumerate(reps) if r["automatic"] == 0]
    cross = [i for i in candidates if any(t[2] == 1 for t in reps[i]["copies"])]
    return list(dict.fromkeys(candidates[:12] + cross[:4]))


def run(times, inputs):
    reps = json.loads((inputs / "representatives.json").read_text())
    hosts = {k: encode(h) for k, h in variants()}
    with TemporaryDirectory() as d:
        exe = Path(d) / "full"
        check_call(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-march=native",
                Path(__file__).parents[1] / "twentytwo/uncapped.cpp",
                "-o",
                exe,
            ]
        )

        def check(i):
            v = reps[i]
            raw = hosts[v["host"]]
            m = v["mask"]
            t = perf_counter()
            result = []
            for planted in [False, True]:
                data = raw
                if planted:
                    terms = [list(map(int, l.split())) for l in raw.splitlines()]
                    a, b = [j for j in range(23) if m >> j & 1][-2:]
                    terms[b] = terms[a].copy()
                    terms[b][0] = 1 if terms[a][0] != 1 else 2
                    terms[a][0] ^= terms[b][0]
                    data = "".join(" ".join(map(str, row)) + "\n" for row in terms)
                row = list(
                    map(
                        int,
                        check_output(
                            [exe], input=data + str(m) + "\n", text=True
                        ).split(),
                    )
                )
                assert row[0] == m and (not planted or not row[1])
                result.append(row)
            times[i] = perf_counter() - t
            return [i, *result]

        with ThreadPoolExecutor(7) as pool:
            return list(pool.map(check, select(reps)))
