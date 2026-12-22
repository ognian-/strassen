"""Four disjoint windows per degree."""

import json
from math import gcd
from time import perf_counter

from ..nine.primes import BUDGET, CONSTANTS, SMALL, eligible_masks, score
from ..twentyfive.primes import (
    ARCHIVE,
    LENGTH,
    Path,
    TemporaryDirectory,
    base,
    build,
    check_output,
)


def run(times, inputs, starts=(1904, 1936, 1968, 2000)):
    data = []
    old = json.loads((ARCHIVE / "primes.json").read_text())
    for d in (4, 5):
        frozen = next(x for x in old if x["degree"] == d and x["start"] == 1136)[
            "selected"
        ]["union"]["constants"]
        for start in starts:
            bases = [base(d, i) for i in range(start, start + LENGTH)]
            good = [c for c in CONSTANTS if d == 4 or gcd(c, 15) == 1]
            masks = {c: eligible_masks([b + c for b in bases], SMALL) for c in good}
            selected = dict(frozen=dict(constants=frozen))
            for name in ("single", "pair", "union", "spectral"):
                selected[name] = dict(
                    constants=sorted(good, key=lambda c: -score(masks[c], name))[
                        :BUDGET
                    ]
                )
            data.append(dict(degree=d, start=start, selected=selected))
    with TemporaryDirectory() as dirname:
        exe = build(dirname, "equal_work", Path(__file__).parents[1] / "twentytwo")
        oracle = build(dirname, "interval", Path(__file__).parents[1] / "thirtyone")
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
            bases = [base(d, a["start"] + i) for i in range(LENGTH)]
            truth = check_output(
                [oracle], input=" ".join(map(str, bases)), text=True
            ).splitlines()
            assert len(truth) == LENGTH
            a["oracle"] = sum(
                sorted((sum(map(int, col)) for col in zip(*truth)), reverse=True)[
                    :BUDGET
                ]
            )
            table = {v: (cost, hit) for v, cost, hit in a["prices"]}
            for r in a["selected"].values():
                rows = [table[b + c] for b in bases for c in r["constants"]]
                assert [v for k, v in rows] == [
                    int(s[(c - 1) // 2]) for s in truth for c in r["constants"]
                ]
                r["hits"] = sum(v for k, v in rows)
                r["divisions"] = sum(k for k, v in rows)
            times[f"ledger{d}/{a['start']}"] = perf_counter() - t
    return data
