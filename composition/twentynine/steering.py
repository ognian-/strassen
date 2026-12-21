from collections import Counter

from ..twentyeight import steering as s
from .common import old


def run(times, inputs):
    panel = s.get("steering")
    data = old("steering")
    a, b = panel["prices"], data["cold"]["prices"]
    equal = s.train(16, panel["front"], a, 1)
    assert equal.pop("prices") == b
    hist = Counter()
    for x, y in zip(a, b, strict=True):
        pairs = list(zip(x, y, strict=True))
        best = min(i + j for i, j in pairs)
        paid = min(pairs, key=lambda p: p[0] + 17 * p[1])
        hist[best - min(x) - min(y), sum(paid) - best] += 1
    return dict(
        front=equal["front"], regret=sorted(hist.items()), examples=equal["examples"]
    )
