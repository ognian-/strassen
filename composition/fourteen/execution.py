"""Charge intermittent monitoring against frozen and rolling baselines."""

import json

from ..campaign13 import ARCHIVE
from ..thirteen import execution as previous
from ..thirteen.execution import yields


def primes(times, inputs):
    return yields(times, inputs, archive=ARCHIVE, frozen_start=560, starts=(592, 624))


def replay(rows, period, phase, setup, elapsed=None):
    total = setup
    decisions = []
    for j, (a, b, c, d, ok) in enumerate(rows):
        if elapsed is not None:
            a, b, c, d = elapsed[j]
        if not j or (period and j % period == phase):
            total += a + b
            accepted = ok
            decisions.append([j, ok])
        total += d if accepted else c
    return total, decisions


def run(times, inputs):
    # Fit a single interval on XIII. Never score a phase using knowledge
    # of the change time. Phase zero is deployed on all twelve fresh streams.
    periods = (0, 1, 2, 3, 4, 5, 6, 8, 12)
    train = json.loads((ARCHIVE / "execution.json").read_text())

    def charge(r, p, offset=0):
        return replay(r["batches"], p, offset, r["training"])[0]

    scores = {p: sum(charge(r, p) for r in train) for p in periods}
    choice = min(scores, key=scores.get)
    switches = (9, 14, 10, 15, 11, 16)
    ledger = {}
    fresh = previous.run(ledger, inputs, start_seed=14101, switches=switches)
    for i, r in enumerate(fresh):
        switch = r["switch"] = switches[i % len(switches)]
        v = ledger[r["seed"]]
        for j, p in enumerate((0, 1), 1):
            if charge(r, p) != r["nodes"][j]:
                raise ArithmeticError("ledger")
        r["prices"] = {p: charge(r, p) for p in periods}
        r["range"] = {
            p: [min(z), max(z)]
            for p in periods
            if (z := [charge(r, p, h) for h in range(max(p, 1))])
        }
        nodes, actions = replay(r["batches"], choice, 0, r["training"])
        r["decisions"] = actions
        r["lag"] = next(
            (j - switch for j, ok in actions if j >= switch and ok != actions[0][1]), None
        )
        v["periods"] = {p: replay(r["batches"], p, 0, v["train"], v["batches"])[0] for p in periods}
    times["paired"] = ledger
    return dict(training=scores, period=choice, streams=fresh)
