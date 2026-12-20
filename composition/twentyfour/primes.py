"""Two changes, arbitrary paid schedules, and truly prospective division budgets."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign22 import ARCHIVE
from ..nine.matrix import build
from ..six.yields import LENGTH, base
from ..thirteen.execution import yields


def prefix(pairs, limit):
    cost = n = h = 0
    for a, b in pairs:
        if cost + a > limit:
            return [h, n, limit - cost, cost, 0]
        cost += a
        h += b
        n += 1
    return [h, n, 0, cost, limit - cost]


def run(times, inputs):
    from ..campaign23 import ARCHIVE as training

    prev = json.loads((training / "primes.json").read_text())
    choices = {}
    for d in (4, 5):
        val = {
            (name, j): sum(
                r["selected"][name]["charged"][j][0] for r in prev if r["degree"] == d
            )
            for name in ("frozen", "single", "pair", "union", "spectral")
            for j in range(3)
        }
        choices[d] = max(val, key=val.get)
    data = yields(
        times, inputs, archive=ARCHIVE, frozen_start=1136, starts=(1232, 1264)
    )
    with TemporaryDirectory() as d:
        exe = build(d, "equal_work", Path(__file__).parents[1] / "twentytwo")
        for a in data:
            t = perf_counter()
            deg = a["degree"]
            limit = a["limit"] = {4: 9000000, 5: 200000000}[deg]
            bs = [base(deg, i) for i in range(a["start"], a["start"] + LENGTH)]
            vals = sorted(
                {
                    b + c
                    for b in bs
                    for r in a["selected"].values()
                    for c in r["constants"]
                }
            )
            raw = check_output([exe], input=" ".join(map(str, vals)), text=True)
            pay = dict(
                zip(
                    vals,
                    [list(map(int, line.split())) for line in raw.splitlines()],
                    strict=True,
                )
            )
            for r in a["selected"].values():
                cs = r["constants"]
                lists = [
                    [pay[b + c] for b in bs for c in cs],
                    [pay[b + c] for b in bs for c in reversed(cs)],
                    [pay[b + c] for c in cs for b in bs],
                ]
                for xs in lists:
                    assert list(map(sum, zip(*xs))) == [r["divisions"], r["hits"]]
                r["charged"] = [prefix(xs, limit) for xs in lists]
            a["policy"] = choices[deg]
            a["prices"] = [[v, *p] for v, p in pay.items()]
            times[f"ledger{deg}/{a['start']}"] = perf_counter() - t
    return data
