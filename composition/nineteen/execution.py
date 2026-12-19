"""Chronological validation with a held-out stopping rule and independent prime counts."""

import json

from ..campaign18 import ARCHIVE
from ..seventeen.execution import old, price


def primes(times, inputs):
    return old.yields(times, inputs, archive=ARCHIVE, frozen_start=880, starts=(912, 944))


def run(times, inputs):
    train = []
    for i in range(14, 18):
        train += json.loads((ARCHIVE.parent / f"campaign{i}/execution.json").read_text())["streams"]
    validation = json.loads((ARCHIVE / "execution.json").read_text())["streams"]

    def loss(streams, k):
        return sum(price(s, (k, k))[0] for s in streams)

    ranked = sorted(range(1, 25), key=lambda k: (loss(train, k), k))
    # Consider the fitted periods in increasing training cost. Stop at
    # the third consecutive validation miss with no recovery.
    history = []
    best = float("inf")
    misses = 0
    for k in ranked:
        z = loss(validation, k)
        history.append([k, loss(train, k), z])
        if z < best:
            chosen = k
            best = z
            misses = 0
        else:
            misses += 1
            if misses == 3:
                break
    switches = (11, 15, 7, 9, 13, 16, 6, 8, 12, 17, 14, 10)
    fresh = old.previous.run(times, inputs, start_seed=19001, switches=switches)
    for r, s in zip(fresh, switches, strict=True):
        r.update(switch=s, prices=[price(r, (i, i))[0] for i in range(1, 25)])
        if [r["prices"][-1], r["prices"][0]] != r["nodes"][1:]:
            raise ArithmeticError("segment")
    totals = [loss(fresh, k) for k in range(1, 25)]
    return dict(
        history=history, chosen=chosen, streams=fresh, totals=totals, score=totals[chosen - 1]
    )
