"""Spend exactly the same division budget for each frozen shortlist."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nine.matrix import build
from ..six.yields import LENGTH, base


def run(times, inputs):
    panels = json.loads((inputs / "primes.json").read_text())
    out = []
    with TemporaryDirectory() as d:
        exe = build(d, "equal_work", Path(__file__).parent)
        for q in panels:
            names = q["selected"]
            budget = min(names[k]["divisions"] for k in ["frozen", "single", "pair", "union"])
            lists = {
                k: [
                    base(q["degree"], x) + c
                    for x in range(q["start"], q["start"] + LENGTH)
                    for c in r["constants"]
                ]
                for k, r in names.items()
            }
            vs = sorted(set().union(*lists.values()))
            lines = check_output([exe], input=" ".join(map(str, vs)), text=True).splitlines()
            pay = dict(zip(vs, [tuple(map(int, line.split())) for line in lines], strict=True))
            result = {}
            for k, xs in lists.items():
                pairs = [pay[x] for x in xs]
                assert list(map(sum, zip(*pairs))) == [names[k]["divisions"], names[k]["hits"]]
                w = h = i = 0
                while i < len(xs) and w + pairs[i][0] <= budget:
                    w += pairs[i][0]
                    h += pairs[i][1]
                    i += 1
                result[k] = [h, i, budget - w if i < len(xs) else 0]
            out.append(dict(degree=q["degree"], start=q["start"], limit=budget, rows=result))
    return out
