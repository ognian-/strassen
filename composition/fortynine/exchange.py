"""Reprice the same suffixes with a cache of repeated queries."""

from ..fortyfive.exchange import run as price
from .common import old


def run(times, inputs):
    log = []
    rows = price(
        times,
        inputs,
        margin=0,
        directory="fortynine",
        tight=True,
        fifth=log,
        depth=6,
        counters=10,
        prefix_limit=None,
    )
    import json

    equal = json.loads(json.dumps(rows)) == old("exchange")["results"]
    assert all(t[7] == t[8] for t in log)
    return dict(cache=log, equal=equal, results=rows)
