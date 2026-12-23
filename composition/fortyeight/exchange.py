"""Enumerate six shared edges and count distinct physical reverse probes."""

from ..fortyfive.exchange import run as price


def run(times, inputs):
    log = []
    rows = price(
        times,
        inputs,
        margin=0,
        directory="fortyeight",
        tight=True,
        fifth=log,
        depth=6,
        counters=6,
        prefix_limit=None,
    )
    return {"results": rows, "cache": log}
