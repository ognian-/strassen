"""Learn admission on a prefix. Charge sample, table build and both scan orders."""

import json
import os

from ..fortyfive.exchange import run as price
from .common import old


def run(times, inputs):
    result = []
    prev = os.getenv("LI_BYTES")
    try:
        for cap in (262144, 1048576, 3145728):
            os.environ["LI_BYTES"] = str(cap)
            log = []
            r = price(
                times,
                inputs,
                margin=0,
                directory="fiftyone",
                tight=True,
                fifth=log,
                depth=6,
                counters=15,
                prefix_limit=None,
            )
            assert json.loads(json.dumps(r)) == old("exchange")["results"]
            assert all(t[7] == t[8] and t[12] <= cap for t in log)
            result.append([cap, log])
    finally:
        if prev is None:
            del os.environ["LI_BYTES"]
        else:
            os.environ["LI_BYTES"] = prev
    return result
