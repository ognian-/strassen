"""Precommit a maximum gap between probes, fit an irregular schedule on XIV."""

import json

from ..campaign14 import ARCHIVE
from ..fourteen import execution as previous


def primes(times, inputs):
    return previous.yields(times, inputs, archive=ARCHIVE, frozen_start=624, starts=(656, 688))


def segment(rows, i, j):
    a, b, c, d, live = rows[i]
    return a + b + sum(r[3 if live else 2] for r in rows[i:j])


def train(streams, cap):
    dp = [(sum(r["training"] for r in streams), [])]
    for j in range(1, 25):
        dp.append(
            min(
                (dp[i][0] + sum(segment(r["batches"], i, j) for r in streams), dp[i][1] + [i])
                for i in range(max(0, j - cap), j)
            )
        )
    return dp[-1]


def run(times, inputs):
    before = json.loads((ARCHIVE / "execution.json").read_text())["streams"]
    cap = 5
    schedules = {c: train(before, c) for c in range(1, 25)}
    probes = schedules[cap][1]
    policies = {str(i): list(range(0, 24, i)) for i in [1, 4, 5, 6, 12, 24]}
    policies["fit"] = probes
    switches = (8, 13, 16, 7, 10, 14, 9, 11, 15, 12, 6, 17)
    fresh = previous.previous.run(times, inputs, start_seed=15001, switches=switches)
    for r, s in zip(fresh, switches, strict=True):
        rows = r["batches"]
        r["prices"] = {
            k: r["training"] + sum(segment(rows, i, j) for i, j in zip(plan, plan[1:] + [24]))
            for k, plan in policies.items()
        }
        if [r["prices"][k] for k in ("24", "1")] != r["nodes"][1:]:
            raise ArithmeticError("price")
        r["switch"] = s
        r["next"] = next((i for i in probes if i >= s), 24)
        r["fit"] = [[j, rows[j][-1]] for j in probes]
    return dict(cap=cap, schedules=schedules, policies=policies, streams=fresh)
