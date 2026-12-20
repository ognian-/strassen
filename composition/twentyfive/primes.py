"""Learn worst regret on three stopping points and verify new schedules from individual bills."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign22 import ARCHIVE
from ..nine.matrix import build
from ..six.yields import LENGTH, base
from ..thirteen.execution import yields
from ..twentyfour.primes import prefix
from .common import get


def score(a):
    bs = [base(a["degree"], i) for i in range(a["start"], a["start"] + LENGTH)]
    pay = {v: (c, h) for v, c, h in a["prices"]}
    scores = {}
    for name, r in a["selected"].items():
        cs = r["constants"]
        orders = [
            [pay[b + c] for b in bs for c in cs],
            [pay[b + c] for b in bs for c in reversed(cs)],
            [pay[b + c] for c in cs for b in bs],
        ]
        for j, q in enumerate(orders):
            assert list(map(sum, zip(*q))) == [r["divisions"], r["hits"]]
            scores[name, j] = [prefix(q, a["limit"] * k // 8) for k in (6, 7, 8)]
            if "charged" in r:
                assert scores[name, j][-1] == r["charged"][j]
    oracle = list(map(max, zip(*[[p[0] for p in t] for t in scores.values()])))
    return {k: [v, [o - p[0] for o, p in zip(oracle, v)]] for k, v in scores.items()}


def run(times, inputs):
    prev = get("primes")
    choices = {}
    trials = {}
    t = perf_counter()
    for d in (4, 5):
        losses = {}
        for a in prev:
            if a["degree"] == d:
                for k, (_, loss) in score(a).items():
                    losses.setdefault(k, []).extend(loss)
        trials[d] = list(losses.items())
        choices[d] = min(losses, key=lambda k: (max(losses[k]), sum(losses[k])))
    times["train"] = perf_counter() - t
    data = yields(
        times, inputs, archive=ARCHIVE, frozen_start=1136, starts=(1296, 1328)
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
            z = score(a)
            a.update(policy=choices[d], trials=list(z.items()))
            times[f"ledger{d}/{a['start']}"] = perf_counter() - t
    return dict(train=trials, windows=data)
