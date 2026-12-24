"""Two-layer extrapolation on interleaved workloads. Recover the physical path IDs."""

import json
import os
from unittest.mock import patch

from ..fortyfive.exchange import run as price
from .common import past


def forecast(t):
    setup, direct, cached = t[9], t[10] + t[13], t[11] + t[14]
    a, b, n = t[17:]
    assert n >= 2 and a > 0 and b > 0
    # The forecast compares two all-layer plans at the observed horizon.
    saved = a - b
    even = 1 + 2 * setup // saved if saved > 0 else None
    yes = even is not None and n >= even
    return [
        even,
        yes,
        direct,
        cached + setup,
        setup + (a + cached if yes else b + direct),
    ]


def series(times, inputs):
    log = []
    caps = [262144, 1048576, 3145728]
    for j in [0, 2, 1]:
        for seed, cap in [(52, caps[j]), (1052, caps[2 - j])]:
            group = []
            with patch.dict(os.environ, LII_BYTES=str(cap), LII_SEED=str(seed)):
                r = price(
                    times,
                    inputs,
                    margin=0,
                    directory="fiftytwo",
                    tight=True,
                    fifth=group,
                    depth=6,
                    counters=18,
                    prefix_limit=None,
                )
            assert json.loads(json.dumps(r)) == past(50, "exchange")["results"]
            assert all(t[7] == t[8] and t[12] <= cap for t in group)
            log.append([seed, cap, group, list(map(forecast, group))])
    return log


def forced(times, inputs):
    with patch.dict(os.environ, LII_FORCE="1"):
        return series(times, inputs)


def run(times, inputs):
    with patch.dict(os.environ):
        os.environ.pop("LII_FORCE", None)
        return {"gated": series(times, inputs), "forced": forced(times, inputs)}
