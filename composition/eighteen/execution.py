"""Refit a time and outcome dependent validation schedule on completed logs."""

import json
from ..campaign17 import ARCHIVE
from ..seventeen.execution import old, price, segment


def primes(times, inputs):
    return old.yields(times, inputs, archive=ARCHIVE, frozen_start=816, starts=(848, 880))


def train(logs):
    # Backward induction on a policy shared by all historical streams.
    # At (i, outcome), minimize over the next probe index on that subsample.
    future = [[0] * len(logs) for _ in range(25)]
    rule = [[] for _ in range(24)]
    for i in reversed(range(24)):
        for y in (False, True):
            ids = [h for h, r in enumerate(logs) if bool(r["batches"][i][-1]) == y]
            if not ids:
                rule[i].append(min(i + 6, 24))
                continue

            def payoff(h, j):
                return segment(logs[h]["batches"], i, j) + future[j][h]

            _, j = min((sum(payoff(h, j) for h in ids), j) for j in range(i + 1, 25))
            for h in ids:
                future[i][h] = payoff(h, j)
            rule[i].append(j)
    return rule


def evaluate(stream, rule):
    total = stream["training"]
    path = []
    i = 0
    while i < 24:
        path.append(i)
        j = rule[i][int(stream["batches"][i][-1])]
        if not i < j <= 24:
            raise ValueError("non-forward edge")
        total += segment(stream["batches"], i, j)
        i = j
    return total, path


def run(times, inputs):
    logs = sum(
        [
            json.loads((ARCHIVE.parent / f"campaign{n}" / "execution.json").read_text())["streams"]
            for n in range(14, 18)
        ],
        [],
    )
    frozen = train(logs)
    period = min(range(1, 25), key=lambda j: sum(price(s, (j, j))[0] for s in logs))
    switches = (15, 11, 8, 17, 7, 10, 14, 9, 12, 16, 6, 13)
    fresh = old.previous.run(times, inputs, start_seed=18001, switches=switches)
    for stream, s in zip(fresh, switches, strict=True):
        rule = train(logs)
        costs = {str(i): price(stream, (i, i))[0] for i in range(1, 25)}
        costs["fixed"] = costs[str(period)]
        costs["frozen"], path = evaluate(stream, frozen)
        costs["online"], probes = evaluate(stream, rule)
        if [costs["24"], costs["1"]] != stream["nodes"][1:]:
            raise ArithmeticError("accounting")
        stream.update(
            switch=s, prices=costs, rule=rule, frozen=path, probes=probes, prior=len(logs)
        )
        logs.append(stream)
    return dict(
        period=period,
        frozen=frozen,
        streams=fresh,
        totals={k: sum(r["prices"][k] for r in fresh) for k in costs},
    )
