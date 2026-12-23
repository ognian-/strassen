"""Reprice the same suffixes with a cache of repeated queries."""

from ..fortyfive.exchange import run as price
from .common import old


def run(times, inputs):
    log = []
    rows = price(
        times,
        inputs,
        margin=0,
        directory="fifty",
        tight=True,
        fifth=log,
        depth=6,
        counters=13,
        prefix_limit=None,
    )
    import json

    equal = json.loads(json.dumps(rows)) == old("exchange")["results"]
    assert equal and all(t[7] == t[8] and t[12] <= 3145728 for t in log)
    return {"cache": log, "equal": equal, "results": rows}
