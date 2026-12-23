"""Common opposite-factor exclusions per three-dimensional subspace."""

from collections import Counter
from itertools import product
from pathlib import Path

from ..fortythree.suppliers import batch, earlier
from .common import get


def run(times, inputs):
    panel = earlier("supplier")
    out = []
    for name, i, s, t, q, _, count, *_ in get("suppliers"):
        record = panel["records"][i][1]
        a, b, c = s[0], q[0], t[0]
        spans = Counter()
        for x, y, z in product(range(7), repeat=3):
            if x == a or y == b or x == y or z in (a, b, c):
                continue
            u, v, w = [(1 << p) | (1 << q) for p, q in zip((a, b, c), (x, y, z))]
            key = tuple(sorted({u, v, w, u ^ v, u ^ w, v ^ w, u ^ v ^ w}))
            if len(key) == 7 and key[0]:
                spans[key] += 1
        assert count % sum(spans.values()) == 0
        data = [v for key in spans for v in [key[0], key[1], key[3]]]
        rows = batch(
            "quotient", [(name, record + data)], times, 1, Path(__file__).parent
        )[name]
        rows = [
            [*r, n * count // sum(spans.values())]
            for r, n in zip(rows, spans.values(), strict=True)
        ]
        out.append([i, count, sum(t[-1] for t in rows if any(t[4:9:2])), rows])
    return out
